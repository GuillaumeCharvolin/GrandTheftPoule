// Scène principale : dessine le monde et transmet les touches du joueur à la simulation.

import Phaser from 'phaser';
import { World } from '../sim/world';
import type { Character } from '../sim/character';
import { drawMapCanvas, makeCharacterTextures, TILE } from './textures';

interface CharView {
  sprite: Phaser.GameObjects.Image;
  facing: Phaser.GameObjects.Image;
  label: Phaser.GameObjects.Text;
}

export const SPEEDS = [1, 10, 60];

export class WorldScene extends Phaser.Scene {
  world!: World;
  speedIndex = 0;
  debug = false;
  private views = new Map<string, CharView>();
  private keys!: Record<string, Phaser.Input.Keyboard.Key>;

  constructor() {
    super('world');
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
    // Accès depuis la console du navigateur et les tests automatiques.
    (window as unknown as { __world: World }).__world = this.world;

    this.textures.addCanvas('carte', drawMapCanvas(this.world.map));
    this.add.image(0, 0, 'carte').setOrigin(0, 0).setDepth(0);
    makeCharacterTextures(this);

    for (const c of this.world.characters) this.views.set(c.id, this.makeView(c));

    const cam = this.cameras.main;
    cam.setBounds(0, 0, this.world.map.width * TILE, this.world.map.height * TILE);
    cam.setZoom(1.5);
    cam.startFollow(this.views.get('joueur')!.sprite, true, 0.15, 0.15);
    cam.roundPixels = true;

    // L'interface (nuit, heure, debug) est dans une scène à part, non zoomée.
    this.scene.launch('ui');

    const kb = this.input.keyboard!;
    this.keys = kb.addKeys('UP,DOWN,LEFT,RIGHT,W,A,S,D,Z,Q,T,TAB') as Record<string, Phaser.Input.Keyboard.Key>;
    kb.addCapture('TAB');
    this.keys.T.on('down', () => { this.speedIndex = (this.speedIndex + 1) % SPEEDS.length; });
    this.keys.TAB.on('down', () => { this.debug = !this.debug; });
  }

  update(_time: number, deltaMs: number): void {
    const k = this.keys;
    const left = k.LEFT.isDown || k.A.isDown || k.Q.isDown;
    const right = k.RIGHT.isDown || k.D.isDown;
    const up = k.UP.isDown || k.W.isDown || k.Z.isDown;
    const down = k.DOWN.isDown || k.S.isDown;
    this.world.intent.move = { x: (right ? 1 : 0) - (left ? 1 : 0), y: (down ? 1 : 0) - (up ? 1 : 0) };

    const dt = Math.min(deltaMs / 1000, 0.1);
    this.world.update(dt * SPEEDS[this.speedIndex]);

    this.syncViews();
  }

  private makeView(c: Character): CharView {
    const sprite = this.add.image(0, 0, `perso_${c.cls}`).setOrigin(0.5, 0.92);
    const facing = this.add.image(0, 0, 'regard').setOrigin(0.5, 0.5).setAlpha(0.8);
    const label = this.add.text(0, 0, c.name, {
      fontFamily: 'monospace', fontSize: '16px', color: '#ffffff', stroke: '#000000', strokeThickness: 3,
    }).setOrigin(0.5, 1).setScale(0.5).setResolution(2);
    if (c.isPlayer) label.setColor('#7fffd4');
    return { sprite, facing, label };
  }

  private syncViews(): void {
    const p = this.world.player;
    for (const c of this.world.characters) {
      const v = this.views.get(c.id)!;
      const visible = !c.offmap;
      v.sprite.setVisible(visible);
      v.facing.setVisible(visible);
      if (!visible) {
        v.label.setVisible(false);
        continue;
      }
      const x = c.pos.x * TILE, y = c.pos.y * TILE;
      const depth = 10 + y;
      v.sprite.setPosition(Math.round(x), Math.round(y + 12)).setDepth(depth);
      v.facing.setPosition(x + c.facing.x * 13, y + 12 + c.facing.y * 7).setRotation(Math.atan2(c.facing.y, c.facing.x)).setDepth(depth - 0.5);

      // On ne voit le nom que des gens proches (ou tout le monde en mode debug).
      const near = Math.hypot(c.pos.x - p.pos.x, c.pos.y - p.pos.y) < 4;
      const showLabel = c.isPlayer || near || this.debug;
      v.label.setVisible(showLabel);
      if (showLabel) {
        const text = this.debug && !c.isPlayer ? `${c.name} · ${c.brain.activityLabel}` : c.name;
        if (v.label.text !== text) v.label.setText(text);
        v.label.setPosition(x, y - 22).setDepth(9000 + y);
      }
    }
  }
}
