import Phaser from 'phaser';
import { WorldScene } from './game/WorldScene';
import { UIScene } from './game/UIScene';

new Phaser.Game({
  type: Phaser.AUTO,
  parent: 'game',
  backgroundColor: '#111111',
  pixelArt: true,
  scale: { mode: Phaser.Scale.RESIZE, width: '100%', height: '100%' },
  scene: [WorldScene, UIScene],
});
