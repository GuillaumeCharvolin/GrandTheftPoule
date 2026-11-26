// Interface par-dessus le monde : voile de nuit, heure, panneau de debug.

import Phaser from 'phaser';
import { CLASS_LABEL } from '../sim/character';
import { daylight, PHASE_LABEL } from '../sim/time';
import { SPEEDS, type WorldScene } from './WorldScene';

export class UIScene extends Phaser.Scene {
  private night!: Phaser.GameObjects.Rectangle;
  private hud!: Phaser.GameObjects.Text;
  private debugText!: Phaser.GameObjects.Text;

  constructor() {
    super('ui');
  }

  create(): void {
    this.night = this.add.rectangle(0, 0, this.scale.width, this.scale.height, 0x0b1030, 1).setOrigin(0, 0);
    this.hud = this.add.text(12, 10, '', textStyle(16));
    this.debugText = this.add.text(12, 40, '', { ...textStyle(12), backgroundColor: '#000000aa', padding: { x: 6, y: 4 } });
    this.scale.on('resize', (size: Phaser.Structs.Size) => this.night.setSize(size.width, size.height));
  }

  update(): void {
    const ws = this.scene.get('world') as WorldScene;
    const world = ws.world;
    const clock = world.clock;
    this.night.setAlpha((1 - daylight(clock.hour)) * 0.8);
    const speed = SPEEDS[ws.speedIndex];
    this.hud.setText(`${clock.label()} · ${PHASE_LABEL[clock.phase]}${speed > 1 ? `   >> x${speed}` : ''}`);

    this.debugText.setVisible(ws.debug);
    if (ws.debug) {
      const lines = world.npcs.map((c) =>
        `${c.name.padEnd(11)} ${CLASS_LABEL[c.cls].padEnd(11)} ${c.offmap ? '(ailleurs) ' : ''}${c.brain.activityLabel}`);
      this.debugText.setText(['[Tab] debug   [T] vitesse du temps', '', ...lines].join('\n'));
    }
  }
}

function textStyle(size: number): Phaser.Types.GameObjects.Text.TextStyle {
  return { fontFamily: 'monospace', fontSize: `${size}px`, color: '#ffffff', stroke: '#000000', strokeThickness: 4 };
}
